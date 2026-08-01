class TwoNumbersList(object):
    def _init_(self):
        self.unique_list = []
        self.carry_over_element = ""
    
    def add_lists(self,l1,l2):
        self.summed_tens_place_list = []
        self.ones_place_list = []
        #first add sums as is to a list
        count = 0
        if len(l1) > len(l2):
            shorter_list = l2
            longer_list = l1
        elif len(l2) > len(l1):
            shorter_list = l1
            longer_list = l2
        else:
            shorter_list = l1
            longer_list = l2

        num_remaining_elements = len(longer_list) - len(shorter_list)
        for num in range(0,len(shorter_list)):
            summed_element =shorter_list[num] + longer_list[num]
            if summed_element >9 and num ==0:
                self.summed_tens_place_list.append(int(str(summed_element)[1]))
                self.ones_place_list.append(0)
                self.ones_place_list.append(int(str(summed_element)[0]))
            elif summed_element >9:
                self.summed_tens_place_list.append(int(str(summed_element)[1]))
                self.ones_place_list.append(int(str(summed_element)[0]))
            else:
                self.summed_tens_place_list.append(summed_element)
                self.ones_place_list.append(0)

        self.summed_tens_place_list.append(longer_list[num_remaining_elements:])
        self.additional_zeros = [0 for i in num_remaining_elements]
        self.ones_place_list = self.ones_place_list + self.additional_zeros

        

    
    



            

    
            


                
        




class_instantiation = TwoNumbersList()
list_sum = class_instantiation.add_lists([8,7,5,4],[9,9,8])